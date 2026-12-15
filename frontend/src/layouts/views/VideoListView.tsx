import { Outlet, useNavigate, useParams } from "react-router";
import VideoLibrary, { type Video } from "../../components/VideoLibrary";
import { useState } from "react";
import VideoListContext from "../../contexts/VideoListContext";

function VideoListView() {
	const { videoId } = useParams();

	const [videoList, setVideoList] = useState<Video[]>([]);

	const navigate = useNavigate();

	const uploadVideo = (newVideo: Video) => {
		setVideoList([...videoList, newVideo]);
	};

	return (
		<>
			<div className="flex-1 flex">
				<VideoListContext value={[videoList, uploadVideo]}>
					<div className="w-80 flex">
						<VideoLibrary
							videoList={videoList.map((video) => {
								return {
									...video,
									active: video.id == videoId,
								};
							})}
							addVideoButtonOnClick={() => {
								navigate(
									videoId ? `/video/${videoId}/new` : "/video/new",
								);
							}}
						/>
					</div>
					<Outlet />
				</VideoListContext>
			</div>
		</>
	);
}

export default VideoListView;
