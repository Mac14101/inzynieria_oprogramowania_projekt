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
import { createMedia } from "../../services/mediaApi";

interface Configuration {
	face: boolean;
	text: boolean;
	voice: boolean;
}

function NewVideoModalView() {
	const [name, setName] = useState("");
	const [file, setFile] = useState<File | null>(null);
	const [configuration, setConfiguration] = useState<Configuration>({
		face: true,
		text: true,
		voice: false,
	});
	const [isSubmitting, setIsSubmitting] = useState(false);
	const [submitError, setSubmitError] = useState<string | null>(null);
	const [nameError, setNameError] = useState<string | null>(null);
	const [fileError, setFileError] = useState<string | null>(null);

	const navigate = useNavigate();

	const [, uploadVideo] = useContext(VideoListContext);

	const handleAddButtonClick = async () => {
		const trimmedName = name.trim();
		let nextNameError: string | null = null;
		let nextFileError: string | null = null;

		if (!trimmedName) {
			nextNameError = "Podaj nazwę materiału.";
		} else if (trimmedName.length > 255) {
			nextNameError = "Nazwa może mieć maksymalnie 255 znaków.";
		}

		if (!file) {
			nextFileError = "Wybierz plik.";
		} else if (file.size === 0) {
			nextFileError = "Wybrany plik jest pusty.";
		} else if (!file.type.startsWith("video/") && !file.type.startsWith("audio/")) {
			nextFileError = "Wybierz plik wideo lub audio.";
		}

		setNameError(nextNameError);
		setFileError(nextFileError);
		setSubmitError(null);

		if (nextNameError || nextFileError) {
			return;
		}

		setIsSubmitting(true);

		try {
			const media = await createMedia(trimmedName, file!, configuration);
			uploadVideo({
				title: media.name,
				id: media.id,
				info: [media.status],
			});
			navigate("..");
		} catch (error) {
			console.error("Nie udało się utworzyć materiału", error);
			setSubmitError("Nie udało się przesłać materiału.");
		} finally {
			setIsSubmitting(false);
		}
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
						<TextField
							id="name"
							value={name}
							onChange={(event) => {
								setName(event.target.value);
								setNameError(null);
							}}
							maxLength={255}
						/>
						{nameError && (
							<p className="mt-1 text-sm text-red-300" role="alert">
								{nameError}
							</p>
						)}
					</div>
					<div>
						<div className="mb-2">
							<FormLabel text="Wybierz plik" htmlFor="file" />
						</div>
						<FileField
							id="file"
							accept="video/*,audio/*"
							onChange={(event) => {
								setFile(event.target.files?.[0] ?? null);
								setFileError(null);
							}}
						/>
						{fileError && (
							<p className="mt-1 text-sm text-red-300" role="alert">
								{fileError}
							</p>
						)}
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
					{submitError && (
						<div
							className="rounded-lg border border-red-500/50 bg-red-950/40 px-3 py-2 text-sm text-red-200"
							role="alert"
						>
							{submitError}
						</div>
					)}
					<div className="flex justify-end gap-4 pt-6 border-t border-slate-800 mt-6">
						<ActionButton
							onClick={handleAddButtonClick}
							disabled={isSubmitting}
						>
							<span className="text-base">
								{isSubmitting
									? "Przesyłanie..."
									: "Dodaj plik i rozpocznij przetwarzanie"}
							</span>
						</ActionButton>
					</div>
				</div>
			</Modal>
		</>
	);
}

export default NewVideoModalView;
