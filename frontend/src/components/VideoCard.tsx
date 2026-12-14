import VideoPlaceholder from "./VideoPlaceholder";

interface VideoCardProps {
	title: string;
	info: string[];
	active?: boolean;
}

function VideoCard({ title, info, active }: VideoCardProps) {
	return (
		<div className={`video-card${active ? " active" : ""}`}>
			<div className="relative w-20 h-12">
				<VideoPlaceholder />
			</div>
			<div className="min-w-0 flex-1">
				<div className="flex items-center justify-between">
					<p className="video-card-title">{title}</p>
				</div>
				<p className="video-card-info">
					{info.map((element, index, array) => {
						return element + (index < array.length ? " " : "");
					})}
				</p>
			</div>
		</div>
	);
}

export default VideoCard;
