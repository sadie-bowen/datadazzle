export default function ChartRenderer({ imageBase64 }) {
  if (!imageBase64) return null;

  return (
    <div className="chart-container">
      <img
        src={`data:image/png;base64,${imageBase64}`}
        alt="Chart visualization"
      />
    </div>
  );
}
