import Link from "next/link";

export default function Home() {
  return (
    <div className="flex flex-col items-center justify-center min-height-screen px-4 text-center">
      <div className="relative">
        <div className="absolute -top-20 -left-20 w-64 h-64 bg-indigo-600/20 blur-[120px] rounded-full" />
        <div className="absolute -bottom-20 -right-20 w-64 h-64 bg-pink-600/20 blur-[120px] rounded-full" />
        
        <h1 className="text-6xl md:text-8xl font-black mb-6 tracking-tighter leading-tight relative z-10">
          Your Personal <br />
          <span className="gradient-text">Knowledge RAG</span>
        </h1>
      </div>

      <p className="max-w-2xl text-lg md:text-xl text-white/60 mb-10 leading-relaxed">
        Upload your private documents and chat with them using isolated multi-user sessions powered by 
        <span className="text-white font-medium"> FastAPI, Supabase, and Groq LLMs.</span>
      </p>

      <div className="flex flex-col sm:flex-row gap-4 relative z-10">
        <Link href="/login" className="btn-primary py-4 px-10 text-lg">
          Get Started
        </Link>
        <Link href="/signup" className="glass py-4 px-10 text-lg hover:bg-white/10 transition-all">
          Create Account
        </Link>
      </div>

      <div className="mt-24 grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl">
        {[
          { title: "Isolated Data", desc: "Each user gets their own secure vector storage." },
          { title: "Fast Inference", desc: "Powered by Groq Llama 3 for lightning fast replies." },
          { title: "Universal Formats", desc: "Support for PDF, TXT, and Docx out of the box." }
        ].map((feat, i) => (
          <div key={i} className="glass p-8 text-left group hover:translate-y-[-5px] transition-all">
            <h3 className="text-xl font-bold mb-3 text-indigo-400">{feat.title}</h3>
            <p className="text-sm opacity-50">{feat.desc}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
