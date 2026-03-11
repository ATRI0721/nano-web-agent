import * as React from 'react';
import { cn } from '@/lib/utils';
import type { Tool } from '@/types/tool';

interface ToolCardProps {
  tool: Tool;
}

export const ToolCard: React.FC<ToolCardProps> = ({
  tool,
}) => {
  const [isExpanded, setIsExpanded] = React.useState(false);
  const [isDescExpanded, setIsDescExpanded] = React.useState(false);
  const [isOverflowing, setIsOverflowing] = React.useState(false);
  const textRef = React.useRef<HTMLParagraphElement>(null);

  const hasParameters = tool.parameters?.properties &&
    Object.keys(tool.parameters.properties).length > 0;

  // 检测文本溢出
  React.useEffect(() => {
    const checkOverflow = () => {
      if (textRef.current) {
        const newOverflowing = textRef.current.scrollWidth > textRef.current.clientWidth;
        setIsOverflowing(newOverflowing);
      }
    };

    // 延迟检测，确保 DOM 已经渲染
    const timeoutId = setTimeout(checkOverflow, 0);
    window.addEventListener('resize', checkOverflow);

    return () => {
      clearTimeout(timeoutId);
      window.removeEventListener('resize', checkOverflow);
    };
  }, [tool.description, isDescExpanded]);

  return (
    <div className="rounded-lg border border-border bg-card shadow-sm hover:shadow-md transition-all w-full overflow-hidden">
      <div className="p-4">
        <div className="flex-1 space-y-2 min-w-0">
          <div className="min-w-0">
            <h4 className="text-sm font-medium text-foreground wrap-break-word">{tool.name}</h4>
            <div className="flex items-start gap-1 mt-1 min-w-0">
              <p
                ref={textRef}
                className={cn(
                  "text-sm text-muted-foreground min-w-0",
                  isDescExpanded ? "whitespace-pre-wrap wrap-break-word" : "truncate"
                )}
              >
                {tool.description}
              </p>
              {isOverflowing && (
                <button
                  onClick={() => setIsDescExpanded(!isDescExpanded)}
                  className="flex-shrink-0 text-muted-foreground hover:text-primary transition-colors mt-0.5 ml-1 cursor-pointer"
                >
                  <span className="text-xs">
                    {isDescExpanded ? '收起' : '展开'}
                  </span>
                </button>
              )}
            </div>
          </div>

          {hasParameters && (
            <div className="space-y-2">
              <button
                onClick={() => setIsExpanded(!isExpanded)}
                className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground transition-colors w-full cursor-pointer"
              >
                <span>参数 ({Object.keys(tool.parameters.properties || {}).length})</span>
                <svg
                  className={cn(
                    "w-4 h-4 transition-transform",
                    isExpanded ? "rotate-90" : ""
                  )}
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                </svg>
              </button>
              <div
                className={cn(
                  "overflow-hidden transition-all duration-200 ease-in-out",
                  isExpanded ? "max-h-96 opacity-100" : "max-h-0 opacity-0"
                )}
              >
                <div className="space-y-2 pl-2 border-l-2 border-muted w-full">
                  {Object.entries(tool.parameters.properties || {}).map(([paramName, paramDef]) => (
                    <div key={paramName} className="space-y-1 min-w-0">
                      <div className="flex items-center gap-2 flex-wrap min-w-0">
                        <span className="font-mono text-xs bg-muted px-2 py-0.5 rounded shrink-0">
                          {paramDef.type}
                        </span>
                        <span className="text-sm font-medium truncate min-w-0" title={paramName}>{paramName}</span>
                        {tool.parameters.required?.includes(paramName) && (
                          <span className="text-xs text-destructive shrink-0">*</span>
                        )}
                      </div>
                      {paramDef.description && (
                        <div className="text-xs text-muted-foreground wrap-break-word">
                          {paramDef.description}
                        </div>
                      )}
                      {paramDef.default !== undefined && (
                        <div className="text-xs text-muted-foreground truncate" title={JSON.stringify(paramDef.default)}>
                          默认值: {JSON.stringify(paramDef.default)}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
