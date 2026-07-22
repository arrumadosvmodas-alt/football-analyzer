import "./styles.css";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Football Analyzer", description: "Análise determinística de partidas" };

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="pt-BR"><body>{children}</body></html>;
}
