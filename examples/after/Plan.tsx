export function Plan({ name, price }: { name: string; price: string }) {
  return (
    <div className="rounded-lg border-2 border-blue-600 p-4">
      <span className="rounded bg-blue-600 px-2 text-white">Recommended</span>
      <h3>{name}</h3>
      <p>{price}</p>
    </div>
  );
}
