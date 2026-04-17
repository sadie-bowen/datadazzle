import { useState } from "react";

export default function TableRenderer({ data }) {
  const [showAll, setShowAll] = useState(false);

  if (!data || data.length === 0) return null;

  const columns = Object.keys(data[0]);
  const rows = showAll ? data : data.slice(0, 20);

  return (
    <div className="table-container">
      <table>
        <thead>
          <tr>
            {columns.map((col) => (
              <th key={col}>{col}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i}>
              {columns.map((col) => (
                <td key={col}>
                  {typeof row[col] === "number"
                    ? Number.isInteger(row[col])
                      ? row[col]
                      : row[col].toFixed(2)
                    : String(row[col] ?? "")}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {data.length > 20 && (
        <button className="show-more-btn" onClick={() => setShowAll(!showAll)}>
          {showAll ? "Show less" : `Show all ${data.length} rows`}
        </button>
      )}
    </div>
  );
}
