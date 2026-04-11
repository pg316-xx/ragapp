"use client";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";

export default function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  
  // Don't show navbar on login/signup pages
  if (pathname === "/login" || pathname === "/signup") return null;

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    router.push("/login");
  };

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 px-6 py-4 flex justify-between items-center glass m-4 rounded-2xl">
      <Link href="/" className="text-xl font-bold gradient-text tracking-tight">RAG.AI</Link>
      
      <div className="flex items-center gap-8 text-sm font-medium opacity-80">
        <Link href="/chat" className={`hover:opacity-100 transition-opacity ${pathname === '/chat' ? 'text-indigo-400' : ''}`}>Chat</Link>
        <Link href="/upload" className={`hover:opacity-100 transition-opacity ${pathname === '/upload' ? 'text-indigo-400' : ''}`}>Upload</Link>
        <Link href="/notes" className={`hover:opacity-100 transition-opacity ${pathname === '/notes' ? 'text-indigo-400' : ''}`}>My Files</Link>
      </div>

      <button onClick={handleLogout} className="text-sm opacity-50 hover:opacity-100 hover:text-red-400 transition-all">
        Sign Out
      </button>
    </nav>
  );
}
