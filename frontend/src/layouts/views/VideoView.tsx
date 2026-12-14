import { useContext } from "react";
import { Navigate, Outlet, useParams } from "react-router";
import VideoListContext from "../../contexts/VideoListContext";
import type { Video } from "../../components/VideoLibrary";

function VideoView() {
	const { videoId } = useParams();
	const videoList = useContext<Video[]>(VideoListContext);
	return (
		<>
			{videoList.find((video) => video.id == videoId) ? null : (
				<Navigate to="/" />
			)}
			<h2>VideoView</h2>
			<span>{videoId}</span>
			<Outlet />
		</>
	);
}

export default VideoView;
