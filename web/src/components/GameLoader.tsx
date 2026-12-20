"use client";

import dynamic from "next/dynamic";

const Game = dynamic(() => import("./Game"), {
  ssr: false,
  loading: () => <div className="overlay"><div className="panel"><p>Starting…</p></div></div>,
});

export default function GameLoader() {
  return <Game />;
}
