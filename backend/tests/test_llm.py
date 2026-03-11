from openai import AsyncOpenAI, AsyncStream
from os import getenv

API_KEY = getenv("OPENAI_API_KEY")
URL = getenv("OPENAI_BASE_URL")
MODEL = getenv("OPENAI_MODEL")

llm = AsyncOpenAI(
    api_key=API_KEY,
    base_url=URL,
    
)

name = "get_weather"
description = "获取指定地点和日期的天气预报，包括温度、天气状况、降水概率和风速等信息"
parameters = {
    "type": "object",
    "properties": {
        "location": {
            "type": "string",
            "description": "城市名称，例如: 北京、上海、Tokyo、New York"
        },
        "date": {
            "type": "string",
            "description": "查询日期，格式: YYYY-MM-DD，默认为明天",
            "pattern": r"^\d{4}-\d{2}-\d{2}$"
        },
        "daysOffset": {
            "type": "integer",
            "description": "相对今天的天数偏移，0=今天，1=明天，2=后天，最大值为16",
            "minimum": 0,
            "maximum": 16
        }
    },
    "required": ["location"]
}

tool = {
    "type": "function",
    "function": {
        "name": name,
        "description": description,
        "parameters": parameters,
    }
}

messages = [
    {
        "role": "user",
        "content": "查询明天北京的天气",
    }
]

async def main():
    stream:AsyncStream = await llm.chat.completions.create(
        model=MODEL,
        messages=messages,
        stream=True,
        tools=[tool],
    )
    async for response in stream:
        c = response.choices[0]
        print(response.choices[0].delta.content)
        if response.choices[0].delta.tool_calls:
            print(response.choices[0].delta.tool_calls[0])
        if c.finish_reason:
            print("="*20+c.finish_reason)

if __name__ == "__main__":
    import asyncio

    asyncio.run(main())