import { Outlet, useNavigate, useParams } from "react-router";
import VideoLibrary, { type Video } from "../../components/VideoLibrary";
import { useEffect, useState } from "react";
import VideoListContext from "../../contexts/VideoListContext";
import { getMediaList } from "../../services/mediaApi";

function VideoListView() {
	const { videoId } = useParams();

	const [videoList, setVideoList] = useState<Video[]>([]);
	const [loadError, setLoadError] = useState<string | null>(null);

	const navigate = useNavigate();

	useEffect(() => {
		const controller = new AbortController();
		setLoadError(null);

		getMediaList(controller.signal)
			.then((mediaList) => {
				setVideoList(
					mediaList.map((media) => ({
						id: media.id,
						title: media.name,
						info: [media.status],
					})),
				);
			})
			.catch((error: unknown) => {
				if (error instanceof DOMException && error.name === "AbortError") {
					return;
				}
				console.error("Nie udało się pobrać listy materiałów", error);
				setLoadError("Nie udało się pobrać listy materiałów.");
			});

		return () => controller.abort();
	}, []);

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
							loadError={loadError}
						/>
					</aside>
					<Outlet />
				</VideoListContext>
			</div>
		</>
	);
}

export default VideoListView;
