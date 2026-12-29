import React from "react";
import {AbsoluteFill, interpolate, useCurrentFrame} from "remotion";

const LINES = [
  "மழை நின்ற பின்னும்",
  "One Skill. Every Story."
];

export const BeginCutLyric: React.FC = () => {
  const frame = useCurrentFrame();
  const idx = Math.min(LINES.length - 1, Math.floor(frame / 90));
  const opacity = interpolate(frame % 90, [0, 15, 75, 90], [0, 1, 1, 0]);
  return (
    <AbsoluteFill style={{backgroundColor: "#0a0a0d", justifyContent: "center", alignItems: "center"}}>
      <h1 style={{color: "#f5c842", fontSize: 56, opacity, textAlign: "center", padding: 48}}>{LINES[idx]}</h1>
    </AbsoluteFill>
  );
};
