export default function NLExplanation({ text }) {
  if (!text) return null;

  return (
    <div className="nl-explanation">
      <span className="explanation-icon">i</span>
      <p>{text}</p>
    </div>
  );
}
