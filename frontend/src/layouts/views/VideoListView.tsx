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
					<aside className="w-80 shrink-0 flex" aria-label="Biblioteka materiałów">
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
					</aside>
					<Outlet />
				</VideoListContext>
			</div>
		</>
	);
}

export default VideoListView;
