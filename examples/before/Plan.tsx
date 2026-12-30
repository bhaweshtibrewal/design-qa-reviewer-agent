export function Plan({ name, price }: { name: string; price: string }) {
  return (
    <div className="border-l-4 border-blue-600 p-4">
      <h3>{name}</h3>
      <p>{price}</p>
    </div>
  );
}
