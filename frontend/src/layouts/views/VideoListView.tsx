import { Outlet, useParams } from "react-router";
import VideoLibrary, { type Video } from "../../components/VideoLibrary";
import { useState } from "react";
import VideoListContext from "../../contexts/VideoListContext";

function VideoListView() {
	const { videoId } = useParams();

	const [videoList, setVideoList] = useState<Video[]>([]);
	const [currentId, setCurrentId] = useState<number>(1);

	const handleAddVideoButtonOnClick = () => {
		setVideoList((list) => [
			...list,
			{
				id: currentId,
				title: `Wideo${currentId}.mp4`,
				info: ["MP4", "1080p", "120 MB"],
			},
		]);
		setCurrentId((id) => id + 1);
	};

	return (
		<>
			<div className="flex-1 flex">
				<VideoListContext value={videoList}>
					<div className="w-80 flex">
						<VideoLibrary
							videoList={videoList.map((video) => {
								return {
									...video,
									active: video.id == videoId,
								};
							})}
							addVideoButtonOnClick={handleAddVideoButtonOnClick}
						/>
					</div>
					<Outlet />
				</VideoListContext>
			</div>
		</>
	);
}

export default VideoListView;
