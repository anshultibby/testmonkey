import type { Metadata } from 'next';
import './globals.css';
import { QueryProvider } from '@/components/QueryProvider';

export const metadata: Metadata = {
  title: '🐒 TestMonkey - Natural Language Browser Testing',
  description: 'AI-powered browser testing with natural language descriptions',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-gradient-to-br from-primary-500 to-secondary-500">
        <QueryProvider>
          {children}
        </QueryProvider>
      </body>
    </html>
  );
}
