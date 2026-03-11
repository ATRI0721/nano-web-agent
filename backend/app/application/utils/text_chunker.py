"""
文本分块器 - 将长文本分割成适合向量数据库的小块

支持多种分块策略：
1. 按字符数分块（CharacterChunker）
2. 按段落分块（ParagraphChunker）
3. 按句子分块（SentenceChunker）
"""

import re
from typing import List, Optional
from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.core.logger import logger


@dataclass
class Chunk:
    """文本块"""
    text: str
    index: int
    metadata: dict


class BaseChunker(ABC):
    """分块器基类"""

    @abstractmethod
    def chunk(self, text: str, **kwargs) -> List[Chunk]:
        """将文本分割成块"""
        pass


class CharacterChunker(BaseChunker):
    """按字符数分块

    适用于：不需要保持句子/段落完整性的场景
    """

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ):
        """
        Args:
            chunk_size: 每块的最大字符数
            chunk_overlap: 块之间的重叠字符数
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be less than chunk_size")

    def chunk(self, text: str, **kwargs) -> List[Chunk]:
        """按字符数分块"""
        if not text:
            return []

        chunks = []
        start = 0
        text_length = len(text)
        chunk_index = 0

        while start < text_length:
            end = start + self.chunk_size
            chunk_text = text[start:end]

            chunks.append(Chunk(
                text=chunk_text,
                index=chunk_index,
                metadata={
                    "start": start,
                    "end": min(end, text_length),
                    "length": len(chunk_text),
                }
            ))

            chunk_index += 1
            start = end - self.chunk_overlap

        logger.debug(f"Split text into {len(chunks)} chunks using CharacterChunker")
        return chunks


class ParagraphChunker(BaseChunker):
    """按段落分块

    适用于：结构化文档，需要保持段落完整性
    """

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        separator: str = "\n\n",
    ):
        """
        Args:
            chunk_size: 每块的最大字符数（软限制）
            chunk_overlap: 块之间的重叠字符数
            separator: 段落分隔符
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separator = separator

    def chunk(self, text: str, **kwargs) -> List[Chunk]:
        """按段落分块"""
        if not text:
            return []

        # 分割段落
        paragraphs = text.split(self.separator)
        paragraphs = [p.strip() for p in paragraphs if p.strip()]

        if not paragraphs:
            return []

        chunks = []
        current_chunk = ""
        current_start = 0
        chunk_index = 0

        for i, para in enumerate(paragraphs):
            para_with_sep = para + self.separator
            potential_length = len(current_chunk) + len(para_with_sep)

            # 如果当前块加上新段落超过限制，保存当前块
            if current_chunk and potential_length > self.chunk_size:
                chunks.append(Chunk(
                    text=current_chunk.strip(),
                    index=chunk_index,
                    metadata={
                        "paragraph_start": current_start,
                        "paragraph_end": i,
                        "paragraph_count": i - current_start,
                    }
                ))

                chunk_index += 1

                # 计算重叠（保留最后几个段落）
                if self.chunk_overlap > 0:
                    overlap_text = current_chunk[-self.chunk_overlap:]
                    # 找到重叠部分的段落边界
                    overlap_paras = overlap_text.split(self.separator)
                    # 从倒数第二个完整段落开始（因为最后一部分可能不完整）
                    if len(overlap_paras) > 2:
                        current_chunk = self.separator.join(overlap_paras[-2:]) + self.separator
                    else:
                        current_chunk = ""
                    current_start = i - 1
                else:
                    current_chunk = ""
                    current_start = i + 1
            else:
                if not current_chunk:
                    current_start = i
                current_chunk += para_with_sep

        # 添加最后一个块
        if current_chunk.strip():
            chunks.append(Chunk(
                text=current_chunk.strip(),
                index=chunk_index,
                metadata={
                    "paragraph_start": current_start,
                    "paragraph_end": len(paragraphs) - 1,
                    "paragraph_count": len(paragraphs) - current_start,
                }
            ))

        logger.debug(f"Split text into {len(chunks)} chunks using ParagraphChunker")
        return chunks


class SentenceChunker(BaseChunker):
    """按句子分块

    适用于：需要保持句子完整性的场景，推荐用于语义搜索
    """

    # 中英文句子分隔符
    SENTENCE_DELIMITERS = [
        r'[.!?]+\s+',  # 英文句号、感叹号、问号
        r'[。！？]+\s*',  # 中文句号、感叹号、问号
        r'[;；]\s+',  # 分号
        r'[……]{1,2}\s*',  # 省略号
        r'[\n\r]+',  # 换行符
    ]

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        min_chunk_size: int = 100,
    ):
        """
        Args:
            chunk_size: 每块的最大字符数
            chunk_overlap: 块之间的重叠字符数
            min_chunk_size: 最小块大小（避免产生太小的块）
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size

    def _split_sentences(self, text: str) -> List[str]:
        """将文本分割成句子"""
        # 合并所有分隔符模式
        pattern = '|'.join(self.SENTENCE_DELIMITERS)

        # 分割句子
        sentences = re.split(pattern, text)

        # 过滤空句子
        sentences = [s.strip() for s in sentences if s.strip()]

        return sentences

    def chunk(self, text: str, **kwargs) -> List[Chunk]:
        """按句子分块"""
        if not text:
            return []

        sentences = self._split_sentences(text)

        if not sentences:
            # 如果无法分割，使用字符分块作为后备
            logger.warning("Failed to split into sentences, falling back to character chunking")
            fallback_chunker = CharacterChunker(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap
            )
            return fallback_chunker.chunk(text)

        chunks = []
        current_chunk = ""
        current_start = 0
        chunk_index = 0
        sentence_count = 0

        for i, sentence in enumerate(sentences):
            sentence = sentence.strip()
            if not sentence:
                continue

            # 尝试添加句子到当前块
            potential_chunk = current_chunk + " " + sentence if current_chunk else sentence

            if len(potential_chunk) <= self.chunk_size:
                current_chunk = potential_chunk
                sentence_count += 1
            else:
                # 当前块已满
                if len(current_chunk) >= self.min_chunk_size:
                    chunks.append(Chunk(
                        text=current_chunk.strip(),
                        index=chunk_index,
                        metadata={
                            "sentence_start": current_start,
                            "sentence_end": i - 1,
                            "sentence_count": sentence_count,
                        }
                    ))
                    chunk_index += 1

                # 处理重叠
                if self.chunk_overlap > 0 and len(current_chunk) > self.min_chunk_size:
                    # 保留部分内容作为重叠
                    overlap_sentences = []
                    overlap_text = current_chunk[-self.chunk_overlap:]
                    # 简单处理：从最后一个完整句子开始
                    overlap_sentences = [sentence]  # 至少包含当前句子

                    current_chunk = " ".join(overlap_sentences)
                    current_start = i
                    sentence_count = len(overlap_sentences)
                else:
                    current_chunk = sentence
                    current_start = i
                    sentence_count = 1

        # 添加最后一个块
        if current_chunk.strip() and len(current_chunk) >= self.min_chunk_size:
            chunks.append(Chunk(
                text=current_chunk.strip(),
                index=chunk_index,
                metadata={
                    "sentence_start": current_start,
                    "sentence_end": len(sentences) - 1,
                    "sentence_count": sentence_count,
                }
            ))

        logger.debug(f"Split text into {len(chunks)} chunks using SentenceChunker")
        return chunks


class TextChunker:
    """文本分块器工厂类

    提供统一的分块接口，支持多种分块策略
    """

    CHUNKER_TYPES = {
        "character": CharacterChunker,
        "paragraph": ParagraphChunker,
        "sentence": SentenceChunker,
    }

    @staticmethod
    def create(
        chunker_type: str = "sentence",
        **kwargs
    ) -> BaseChunker:
        """
        创建分块器实例

        Args:
            chunker_type: 分块器类型 ("character", "paragraph", "sentence")
            **kwargs: 传递给具体分块器的参数

        Returns:
            分块器实例
        """
        chunker_type = chunker_type.lower()

        if chunker_type not in TextChunker.CHUNKER_TYPES:
            raise ValueError(
                f"Unknown chunker type: {chunker_type}. "
                f"Available types: {list(TextChunker.CHUNKER_TYPES.keys())}"
            )

        chunker_class = TextChunker.CHUNKER_TYPES[chunker_type]
        return chunker_class(**kwargs)

    @staticmethod
    def chunk_text(
        text: str,
        chunker_type: str = "sentence",
        **kwargs
    ) -> List[Chunk]:
        """
        便捷方法：直接对文本进行分块

        Args:
            text: 要分块的文本
            chunker_type: 分块器类型
            **kwargs: 传递给分块器的参数

        Returns:
            分块结果列表
        """
        chunker = TextChunker.create(chunker_type, **kwargs)
        return chunker.chunk(text)
