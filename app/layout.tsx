import "./style.css";
export const metadata = { title: "VaxGuard AI · Cold chain operations" };
export default function Root({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
