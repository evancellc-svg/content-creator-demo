import React from "react";
import { Composition } from "remotion";
import { SampleGrowth } from "./SampleGrowth";

const FPS = 30;
const DURATION_FRAMES = 360; // 12 seconds

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="SampleGrowth"
      component={SampleGrowth}
      durationInFrames={DURATION_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{}}
    />
  );
};
