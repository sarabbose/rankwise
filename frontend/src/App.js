import React from "react";
import { Routes, Route, NavLink, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Search, BarChart3, LineChart, LayoutGrid, BookOpen } from "lucide-react";

import Landing from "./pages/Landing";
import Dashboard from "./pages/Dashboard";
import SearchPage from "./pages/Search";
import Ranking from "./pages/Ranking";
import Analytics from "./pages/Analytics";

const NAV = [
  { to: "/dashboard", label: "Platform", icon: LayoutGrid },
  { to: "/ranking", label: "Ranking", icon: LineChart },
  { to: "/analytics", label: "Analytics", icon: BarChart3 },
  { to: "/docs", label: "Documentation", icon: BookOpen },
];

function Navbar() {
  const navigate = useNavigate();
  return (
    <motion.nav
      initial={{ y: -24, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.4 }}
      className="fixed top-4 inset-x-0 z-50 flex justify-center px-4"
    >
      <div className="glass border border-line shadow-glass rounded-2xl px-4 py-2.5
                      flex items-center gap-2 sm:gap-5 max-w-3xl w-full">
        <NavLink to="/" className="flex items-center gap-2 pr-2">
          <span className="grid place-items-center w-7 h-7 rounded-lg bg-accent text-white">
            <Search size={15} />
          </span>
          <span className="font-display font-bold text-ink text-lg tracking-tight">
            RankWise
          </span>
        </NavLink>
        <div className="hidden sm:flex items-center gap-1 ml-auto">
          {NAV.map((n) => (
            <NavLink
              key={n.to}
              to={n.to}
              className={({ isActive }) =>
                `px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive ? "text-accent bg-blue-50" : "text-muted hover:text-ink"
                }`
              }
            >
              {n.label}
            </NavLink>
          ))}
        </div>
        <button
          onClick={() => navigate("/search")}
          className="ml-auto sm:ml-0 btn-primary !py-1.5 !px-4 text-sm"
        >
          Explore Demo
        </button>
      </div>
    </motion.nav>
  );
}

export default function App() {
  return (
    <div className="min-h-screen">
      <Navbar />
      <main className="pt-24 pb-20 px-4 sm:px-6 max-w-6xl mx-auto">
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/search" element={<SearchPage />} />
          <Route path="/ranking" element={<Ranking />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/docs" element={<Ranking />} />
        </Routes>
      </main>
    </div>
  );
}
