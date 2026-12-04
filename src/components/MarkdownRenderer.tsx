import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

interface MarkdownRendererProps {
  content: string;
}

export function MarkdownRenderer({ content }: MarkdownRendererProps) {
  return (
    <div className="alia-markdown text-[15.5px] sm:text-[16px] leading-[1.7] tracking-[0.005em] text-[#F1F5F9] break-words">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          p: ({ children }) => (
            <p className="mb-3 last:mb-0 text-[#F1F5F9]">{children}</p>
          ),
          h1: ({ children }) => (
            <h1 className="text-2xl font-bold tracking-tight text-[#F8FAFC] mt-5 mb-3">
              {children}
            </h1>
          ),
          h2: ({ children }) => (
            <h2 className="text-xl font-semibold tracking-tight text-[#F8FAFC] mt-4 mb-2.5">
              {children}
            </h2>
          ),
          h3: ({ children }) => (
            <h3 className="text-lg font-semibold text-[#F8FAFC] mt-3.5 mb-2">
              {children}
            </h3>
          ),
          ul: ({ children }) => (
            <ul className="list-disc pl-6 mb-3 space-y-1.5 text-[#F1F5F9]">
              {children}
            </ul>
          ),
          ol: ({ children }) => (
            <ol className="list-decimal pl-6 mb-3 space-y-1.5 text-[#F1F5F9]">
              {children}
            </ol>
          ),
          li: ({ children }) => <li className="text-[#F1F5F9]">{children}</li>,
          a: ({ href, children }) => (
            <a
              href={href}
              target="_blank"
              rel="noopener noreferrer"
              className="text-[#60A5FA] underline underline-offset-2 hover:text-[#93C5FD] transition-colors"
            >
              {children}
            </a>
          ),
          blockquote: ({ children }) => (
            <blockquote className="border border-[#262B36] bg-[#12151B] rounded-lg px-4 py-2.5 text-[#CBD5E1] my-3">
              {children}
            </blockquote>
          ),
          pre: ({ children }) => (
            <pre className="bg-[#090B0E] border border-[#242934] rounded-[10px] p-4 my-3 overflow-x-auto font-mono text-[13.5px] leading-relaxed text-[#E2E8F0]">
              {children}
            </pre>
          ),
          code: ({ className, children, ...props }) => {
            const isBlock = Boolean(className);
            if (isBlock) {
              return (
                <code className={`${className} font-mono text-[#E2E8F0]`} {...props}>
                  {children}
                </code>
              );
            }
            return (
              <code
                className="bg-[#090B0E] border border-[#242934] px-1.5 py-0.5 rounded font-mono text-[0.875em] text-[#E2E8F0]"
                {...props}
              >
                {children}
              </code>
            );
          },
          table: ({ children }) => (
            <div className="overflow-x-auto my-3 rounded-lg border border-[#262B36]">
              <table className="min-w-full border-collapse text-sm tabular-nums">
                {children}
              </table>
            </div>
          ),
          th: ({ children }) => (
            <th className="border-b border-r last:border-r-0 border-[#262B36] bg-[#1B202A] px-3 py-2 text-left font-semibold text-[#F8FAFC]">
              {children}
            </th>
          ),
          td: ({ children }) => (
            <td className="border-b border-r last:border-r-0 border-[#262B36] px-3 py-2 text-[#E2E8F0]">
              {children}
            </td>
          ),
          hr: () => <hr className="border-[#242934] my-4" />,
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
