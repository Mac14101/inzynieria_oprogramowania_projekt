import {
	CheckIcon,
	PlusIcon,
	ScanSmileyIcon,
	TextAaIcon,
	VideoIcon,
	WaveformIcon,
	XIcon,
} from "@phosphor-icons/react";
import { ButtonOutline } from "../../components/Buttons";
import {
	HeaderPrimary,
	HeaderSecondary,
	HeaderTertiary,
} from "../../components/Headers";
import VideoCard from "../../components/VideoCard";
import Box from "../../components/Box";

function DemoView() {
	return (
		<>
			<div className="flex-1 flex">
				<div className="w-80 bg-slate-900 border-b-0 border-r border-slate-800 p-4 flex flex-col gap-4 shrink-0">
					<div className="flex flex-col space-y-4 mb-4">
						<HeaderSecondary text="Biblioteka materiałów" />
						<ButtonOutline
							onClick={(event) => {
								document.querySelector("#file").click();
							}}
						>
							<span className="flex items-center justify-center gap-x-1 text-base">
								<PlusIcon size={16} weight="bold" />
								Dodaj materiał
							</span>
						</ButtonOutline>
					</div>
					<div className="flex flex-col space-y-3">
						<VideoCard
							title="Wideo1.mp4"
							info={["MP4", "1080p", "120MB"]}
							active={true}
						/>
						<VideoCard
							title="Wideo2.mp4"
							info={["MP4", "1080p", "120MB"]}
						/>
					</div>
				</div>
				<div className="flex-1 flex gap-4 p-6">
					<div className="flex-col flex-1">
						<div className="flex items-end gap-3 mb-4">
							<VideoIcon size={28} weight="bold" />
							<HeaderPrimary text="Wideo1.mp4" />
						</div>
						<div className="aspect-video rounded-xl overflow-hidden bg-linear-to-br from-stone-600 via-slate-700 to-slate-800 border border-slate-800 shadow-2xl select-none group"></div>
					</div>
					<div className="flex-col w-100">
						<Box>
							<div className="mb-4">
								<HeaderTertiary text="Konfiguracja pseudonimizacji" />
							</div>
							<div className="flex flex-col gap-3">
								<div className="flex items-center justify-between bg-slate-800/80 border border-slate-700/80 rounded-xl px-4 py-3">
									<div className="flex items-center gap-3">
										<ScanSmileyIcon size={24} />
										<span className="text-sm font-medium text-slate-100">
											Twarze
										</span>
									</div>
									<span className="text-teal-500">
										<CheckIcon size={28} weight="fill" />
									</span>
								</div>
								<div className="flex items-center justify-between bg-slate-800/80 border border-slate-700/80 rounded-xl px-4 py-3">
									<div className="flex items-center gap-3">
										<TextAaIcon size={24} />
										<span className="text-sm font-medium text-slate-100">
											Tekst i tablice
										</span>
									</div>
									<span className="text-teal-500">
										<CheckIcon size={28} weight="fill" />
									</span>
								</div>
								<div className="flex items-center justify-between bg-slate-800/80 border border-slate-700/80 rounded-xl px-4 py-3">
									<div className="flex items-center gap-3">
										<WaveformIcon size={24} />
										<span className="text-sm font-medium text-slate-100">
											Tekst i tablice
										</span>
									</div>
									<span className="text-red-500">
										<XIcon size={28} weight="fill" />
									</span>
								</div>
							</div>
						</Box>
					</div>
				</div>
			</div>
			<input
				type="file"
				id="file"
				hidden
				onChange={(event) => {
					console.log(event.target.files);
				}}
				accept=".mp4"
			/>
		</>
	);
}

export default DemoView;
