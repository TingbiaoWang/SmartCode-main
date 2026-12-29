export default function TutorMarkdown({ text }) {
  const blocks = parseStreamedMarkdown(text);
  return (
    <div className="space-y-2">
      {blocks.map((b, i) => {
        if (b.kind === 'h2' || b.kind === 'h3') {
          return <p key={i} className="font-semibold text-indigo-800">{b.text}</p>;
        }
        if (b.kind === 'code') {
          return (
            <pre
              key={i}
              translate="no"
              className="notranslate bg-gray-900 text-green-300 text-xs font-mono p-2 rounded overflow-x-auto whitespace-pre"
            >
              {b.text}
            </pre>
          );
        }
        return <p key={i} className="whitespace-pre-line">{b.text}</p>;
      })}
    </div>
  );
}

function parseStreamedMarkdown(text) {
  const blocks = [];
  let buf = '';
  const flushPara = () => {
    if (buf.trim()) blocks.push({ kind: 'p', text: buf.trim() });
    buf = '';
  };
  const lines = text.split('\n');
  for (let li = 0; li < lines.length; li++) {
    const line = lines[li];
    if (line.startsWith('```')) {
      flushPara();
      // collect until next ``` or end
      const fenceParts = [];
      li++;
      while (li < lines.length && !lines[li].startsWith('```')) {
        fenceParts.push(lines[li]);
        li++;
      }
      blocks.push({ kind: 'code', text: fenceParts.join('\n') });
      continue;
    }
    if (line.startsWith('## ')) {
      flushPara();
      blocks.push({ kind: 'h2', text: line.slice(3).trim() });
      continue;
    }
    if (line.startsWith('### ')) {
      flushPara();
      blocks.push({ kind: 'h3', text: line.slice(4).trim() });
      continue;
    }
    if (line.trim() === '') {
      flushPara();
      continue;
    }
    buf += (buf ? '\n' : '') + line;
  }
  flushPara();
  return blocks;
}
