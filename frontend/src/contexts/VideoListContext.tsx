import { createContext } from "react";
import type { Video } from "../components/VideoLibrary";

const VideoListContext = createContext<[Video[],(video:Video)=>void]>([[],()=>{}]);

export default VideoListContext;
