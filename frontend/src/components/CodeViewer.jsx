import { useState } from "react";
import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { oneLight } from "react-syntax-highlighter/dist/esm/styles/prism";

export default function CodeViewer({ code }) {
  const [open, setOpen] = useState(false);

  if (!code) return null;

  return (
    <div className="code-viewer">
      <button className="code-toggle" onClick={() => setOpen(!open)}>
        {open ? "Hide Code" : "Show Code"}
      </button>
      {open && (
        <SyntaxHighlighter language="python" style={oneLight}>
          {code}
        </SyntaxHighlighter>
      )}
    </div>
  );
}
