import { PlusIcon } from "@phosphor-icons/react";
import { ButtonOutline } from "./Buttons";
import { HeaderSecondary } from "./Headers";
import VideoCard from "./VideoCard";
import { Link } from "react-router";

interface Video {
	id: string | number;
	title: string;
	info: string[];
	active?: boolean;
}

interface VideoLibraryProps {
	videoList?: Video[];
	addVideoButtonOnClick: (event: React.MouseEvent<HTMLButtonElement>) => void;
	loadError?: string | null;
}

function VideoLibrary({
	videoList = [],
	addVideoButtonOnClick,
	loadError,
}: VideoLibraryProps) {
	return (
		<div className="video-library">
			<div className="flex flex-col space-y-4 mb-4">
				<HeaderSecondary text="Biblioteka materiałów" />
				<ButtonOutline onClick={addVideoButtonOnClick}>
					<span className="flex items-center justify-center gap-x-1 text-base">
						<PlusIcon size={16} weight="bold" />
						Dodaj materiał
					</span>
				</ButtonOutline>
			</div>
			{loadError && (
				<div
					className="rounded-lg border border-red-500/50 bg-red-950/40 px-3 py-2 text-sm text-red-200"
					role="alert"
				>
					{loadError}
				</div>
			)}
			<div className="flex flex-col space-y-3">
				{videoList.map((video, index) => (
					<Link to={`./${video.id}`} key={index}>
						<VideoCard
							title={video.title}
							info={video.info}
							active={video.active}
						/>
					</Link>
				))}
			</div>
		</div>
	);
}

export default VideoLibrary;

export type { Video };
