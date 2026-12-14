import { createContext } from "react";
import type { Video } from "../components/VideoLibrary";

const VideoListContext = createContext<Video[]>([]);

export default VideoListContext;
