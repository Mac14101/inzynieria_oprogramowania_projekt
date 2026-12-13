interface VideoCardProps {
	title: string;
	info: string[];
	active?: boolean;
}

function VideoCard({ title, info, active }: VideoCardProps) {
	return (
		<div className={`video-card${active ? " active" : ""}`}>
			<div className="relative w-20 h-12 rounded-lg bg-linear-to-br from-stone-600 via-slate-700 to-slate-900 border border-slate-700 overflow-hidden shrink-0 flex items-center justify-center"></div>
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
