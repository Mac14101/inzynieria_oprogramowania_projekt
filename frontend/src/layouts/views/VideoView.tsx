import { useContext, useEffect } from "react";
import { Outlet, useNavigate, useParams } from "react-router";
import VideoListContext from "../../contexts/VideoListContext";
import type { Video } from "../../components/VideoLibrary";
import { HeaderPrimary, HeaderTertiary } from "../../components/Headers";
import {
	CarIcon,
	ScanSmileyIcon,
	TextAaIcon,
	VideoIcon,
	WaveformIcon,
} from "@phosphor-icons/react";
import VideoPlaceholder from "../../components/VideoPlaceholder";
import Box from "../../components/Box";
import ConfigLabel from "../../components/ConfigLabel";

interface Configuration {
	face: boolean;
	text: boolean;
	voice: boolean;
}

function VideoView() {
	const configuration: Configuration = {
		face: true,
		text: true,
		voice: false,
	};

	const { videoId } = useParams();
	const [videoList, uploadVideo] =
		useContext<[Video[], (video: Video) => void]>(VideoListContext);
	const video = videoList.find((video) => video.id == videoId);
	const navigate = useNavigate();

	useEffect(() => {
		if (!video) {
			navigate("/");
		}
	}, [video, navigate]);

	return (
		<>
			<div className="flex flex-1 gap-5 p-6">
				<div className="flex-1 flex flex-col">
					<div className="flex flex-wrap items-center justify-between gap-3 mb-4">
						<div className="flex items-center gap-2.5">
							<VideoIcon size={28} weight="bold" />
							<HeaderPrimary text={video?.title} />
						</div>
						<div></div>
					</div>
					<div>
						<VideoPlaceholder />
					</div>
				</div>
				<div className="w-100 flex flex-col gap-6">
					<Box>
						<div className="mb-4">
							<HeaderTertiary text="Konfiguracja pseudonimizacji" />
						</div>
						<div className="flex flex-col gap-3">
							<ConfigLabel active={configuration.face}>
								<span className="text-3xl">
									<ScanSmileyIcon />
								</span>
								<span className="text-sm font-medium text-slate-100">
									Twarze
								</span>
							</ConfigLabel>
							<ConfigLabel active={configuration.text}>
								<span className="text-3xl">
									<TextAaIcon />
								</span>
								<span className="text-sm font-medium text-slate-100">
									Tekst i tablice
								</span>
							</ConfigLabel>
							<ConfigLabel active={configuration.voice}>
								<span className="text-3xl">
									<WaveformIcon />
								</span>
								<span className="text-sm font-medium text-slate-100">
									Głos
								</span>
							</ConfigLabel>
						</div>
					</Box>
					<Box>
						<div className="mb-4">
							<HeaderTertiary text="Statystyki przetwarzania" />
						</div>
						<div className="flex flex-col gap-3">
							<div className="flex justify-between">
								<div className="flex gap-2.5 items-center">
									<span className="text-xl text-slate-400">
										<ScanSmileyIcon />
									</span>
									<span className="text-sm font-medium text-slate-100">
										Wykryte twarze
									</span>
								</div>
								<span className="text-base font-medium text-slate-100">
									12
								</span>
							</div>
							<div className="flex justify-between">
								<div className="flex gap-2.5 items-center">
									<span className="text-xl text-slate-400">
										<TextAaIcon />
									</span>
									<span className="text-sm font-medium text-slate-100">
										Wykryty tekst
									</span>
								</div>
								<span className="text-base font-medium text-slate-100">
									3
								</span>
							</div>
							<div className="flex justify-between">
								<div className="flex gap-2.5 items-center">
									<span className="text-xl text-slate-400">
										<CarIcon weight="fill" />
									</span>
									<span className="text-sm font-medium text-slate-100">
										Wykryte tablice rejestracyjne
									</span>
								</div>
								<span className="text-base font-medium text-slate-100">
									1
								</span>
							</div>
						</div>
					</Box>
				</div>
			</div>
			<Outlet />
		</>
	);
}

export default VideoView;
