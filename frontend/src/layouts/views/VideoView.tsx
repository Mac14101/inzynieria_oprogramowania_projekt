import { Outlet, useParams } from "react-router";

function VideoView() {
	const { videoId } = useParams();
	return (
		<>
			<h2>VideoView</h2>
			<span>{videoId}</span>
			<Outlet />
		</>
	);
}

export default VideoView;
