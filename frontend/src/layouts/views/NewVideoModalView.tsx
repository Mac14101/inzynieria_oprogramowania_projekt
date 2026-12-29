import {
	ScanSmileyIcon,
	TextAaIcon,
	WaveformIcon,
	XIcon,
} from "@phosphor-icons/react";
import { Link, useNavigate } from "react-router";
import { ActionButton } from "../../components/Buttons";
import FileField from "../../components/FileField";
import FormLabel from "../../components/FormLabel";
import { HeaderPrimary, HeaderSecondary } from "../../components/Headers";
import Modal from "../../components/Modal";
import Switch from "../../components/Switch";
import TextField from "../../components/TextField";
import { useContext, useState } from "react";
import VideoListContext from "../../contexts/VideoListContext";

interface Configuration {
	face: boolean;
	text: boolean;
	voice: boolean;
}

function NewVideoModalView() {
	const [configuration, setConfiguration] = useState<Configuration>({
		face: true,
		text: true,
		voice: false,
	});

	const navigate = useNavigate();

	const [, uploadVideo] = useContext(VideoListContext);

	const handleAddButtonClick = () => {
		const id = localStorage.getItem("currentVideoId") || 1;
		uploadVideo({
			title: `wideo${id}.mp4`,
			id,
			info: ["mp4", "1080p", "120MB"],
		});
		localStorage.setItem("currentVideoId", (Number(id) + 1).toString());
		navigate("..");
	};

	return (
		<>
			<Modal label="Dodaj materiał do pseudonimizacji" onClose={() => navigate("..")}>
				<div className="w-full max-w-140 max-h-[calc(100vh-2rem)] overflow-y-auto flex flex-col space-y-5">
					<div className="flex justify-between items-center pb-4 border-b border-slate-800">
						<HeaderPrimary text="Dodaj materiał do pseudonimizacji" />
						<Link
							to="/.."
							className="text-slate-500 hover:text-slate-200 transition-colors text-3xl cursor-pointer"
							aria-label="Zamknij"
						>
							<XIcon weight="bold" />
						</Link>
					</div>
					<div>
						<div className="mb-2">
							<FormLabel text="Nazwa pliku" htmlFor="name" />
						</div>
						<TextField id="name" />
					</div>
					<div>
						<div className="mb-2">
							<FormLabel text="Wybierz plik" htmlFor="file" />
						</div>
						<FileField id="file" />
					</div>
					<div className="flex flex-col space-y-3 mt-4">
						<HeaderSecondary text="Konfiguracja pseudonimizacji" />
						<div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-2">
							<div className="bg-slate-800/80 border border-slate-700/80 rounded-xl px-3 py-2">
								<Switch
									label="Pseudonimizacja twarzy"
									isActive={() => configuration.face}
									onClick={() => {
										setConfiguration((configuration) => {
											return {
												...configuration,
												face: !configuration.face,
											};
										});
									}}
								>
									<span className="text-2xl text-slate-100">
										<ScanSmileyIcon />
									</span>
									<span className="text-sm font-medium text-slate-100">
										Twarze
									</span>
								</Switch>
							</div>
							<div className="bg-slate-800/80 border border-slate-700/80 rounded-xl px-3 py-2">
								<Switch
									label="Pseudonimizacja tekstu"
									isActive={() => configuration.text}
									onClick={() => {
										setConfiguration((configuration) => {
											return {
												...configuration,
												text: !configuration.text,
											};
										});
									}}
								>
									<span className="text-2xl text-slate-100">
										<TextAaIcon />
									</span>
									<span className="text-sm font-medium text-slate-100">
										Tekst
									</span>
								</Switch>
							</div>
							<div className="bg-slate-800/80 border border-slate-700/80 rounded-xl px-3 py-2">
								<Switch
									label="Pseudonimizacja głosu"
									isActive={() => configuration.voice}
									onClick={() => {
										setConfiguration((configuration) => {
											return {
												...configuration,
												voice: !configuration.voice,
											};
										});
									}}
								>
									<span className="text-2xl text-slate-100">
										<WaveformIcon />
									</span>
									<span className="text-sm font-medium text-slate-100">
										Głos
									</span>
								</Switch>
							</div>
						</div>
					</div>
					<div className="flex justify-end gap-4 pt-6 border-t border-slate-800 mt-6">
						<ActionButton onClick={handleAddButtonClick}>
							<span className="text-base">
								Dodaj plik i rozpocznij przetwarzanie
							</span>
						</ActionButton>
					</div>
				</div>
			</Modal>
		</>
	);
}

export default NewVideoModalView;
