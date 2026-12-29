import {makeScene2D, Txt} from "@motion-canvas/2d";
import {createRef, waitFor} from "@motion-canvas/core";

export default makeScene2D(function* (view) {
  view.fill("#0a0a0d");
  const title = createRef<Txt>();
  view.add(<Txt ref={title} text={"BEGIN CUT Lyric Studio"} fill={"#f5c842"} fontSize={58} opacity={0} />);
  yield* title().opacity(1, 0.8);
  yield* waitFor(2.0);
  yield* title().opacity(0, 0.6);
});
