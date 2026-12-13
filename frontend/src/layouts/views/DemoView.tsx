import { useEffect, useRef, useState, type ChangeEvent } from "react";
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

const DEFAULT_PSEUDONYMIZATION_CONFIG = {
	blurPlates: true,
	blurFaces: true,
	blurAudio: false,
};

type VideoItem = {
	title: string;
	info: string[];
	videoUrl: string | null;
};

function formatFileSize(bytes: number) {
	if (!Number.isFinite(bytes) || bytes <= 0) {
		return "0 MB";
	}
	const mb = bytes / (1024 * 1024);
	return mb >= 1 ? `${mb.toFixed(1)} MB` : `${(bytes / 1024).toFixed(0)} KB`;
}

function getExtensionLabel(filename = ""): string {
	const parts = filename.split(".");
	return parts.length > 1 ? (parts.pop() ?? "").toUpperCase() : "MP4";
}

async function extractErrorMessage(response: Response): Promise<string> {
	try {
		const data: unknown = await response.json();
		if (typeof data !== "object" || data === null || !("detail" in data)) {
			return `Błąd żądania (kod ${response.status}).`;
		}

		const detail = data.detail;
		if (typeof detail === "string") {
			return detail;
		}
		if (Array.isArray(detail)) {
			return detail
				.map((item: unknown) =>
					typeof item === "object" &&
					item !== null &&
					"msg" in item &&
					typeof item.msg === "string"
						? item.msg
						: null,
				)
				.filter((message): message is string => message !== null)
				.join(", ");
		}
	} catch {
		// Brak poprawnego JSON-a w odpowiedzi
	}
	return `Błąd żądania (kod ${response.status}).`;
}

function DemoView() {
	const fileInputRef = useRef<HTMLInputElement>(null);
	const videoUrlRef = useRef<string | null>(null);
	const selectedFileRef = useRef<File | null>(null);

	const [videoItem, setVideoItem] = useState<VideoItem | null>(null);
	const [isProcessing, setIsProcessing] = useState(false);
	const [errorMessage, setErrorMessage] = useState<string | null>(null);
	const [config, setConfig] = useState<
		typeof DEFAULT_PSEUDONYMIZATION_CONFIG
	>(DEFAULT_PSEUDONYMIZATION_CONFIG);

	useEffect(() => {
		return () => {
			if (videoUrlRef.current) {
				URL.revokeObjectURL(videoUrlRef.current);
			}
		};
	}, []);

	const replaceVideoUrl = (nextUrl: string | null) => {
		if (videoUrlRef.current) {
			URL.revokeObjectURL(videoUrlRef.current);
		}
		videoUrlRef.current = nextUrl;
	};

	const processVideo = async (
		selectedFile: File,
		activeConfig: typeof DEFAULT_PSEUDONYMIZATION_CONFIG,
	) => {
		replaceVideoUrl(null);
		setErrorMessage(null);
		setIsProcessing(true);
		setVideoItem({
			title: selectedFile.name,
			info: [
				getExtensionLabel(selectedFile.name),
				formatFileSize(selectedFile.size),
			],
			videoUrl: null,
		});

		const formData = new FormData();
		formData.append("file", selectedFile);
		formData.append("blur_plates", String(activeConfig.blurPlates));
		formData.append("blur_faces", String(activeConfig.blurFaces));
		formData.append("blur_voice", String(activeConfig.blurAudio));

		try {
			const response = await fetch("/api/video/blur", {
				method: "POST",
				body: formData,
			});

			if (!response.ok) {
				const message = await extractErrorMessage(response);
				throw new Error(message);
			}

			const processedBlob = await response.blob();
			const objectUrl = URL.createObjectURL(processedBlob);
			replaceVideoUrl(objectUrl);

			setVideoItem({
				title: selectedFile.name,
				info: [
					getExtensionLabel(selectedFile.name),
					formatFileSize(processedBlob.size || selectedFile.size),
				],
				videoUrl: objectUrl,
			});
		} catch (error) {
			replaceVideoUrl(null);
			setVideoItem((prev) => (prev ? { ...prev, videoUrl: null } : null));
			setErrorMessage(
				error instanceof Error
					? error.message
					: "Wystąpił błąd podczas wysyłania lub przetwarzania wideo.",
			);
		} finally {
			setIsProcessing(false);
		}
	};

	const handleFileChange = async (event: ChangeEvent<HTMLInputElement>) => {
		const selectedFile = event.target.files?.[0];
		event.target.value = "";

		if (!selectedFile) {
			return;
		}

		selectedFileRef.current = selectedFile;
		const activeConfig = { ...DEFAULT_PSEUDONYMIZATION_CONFIG };
		setConfig(activeConfig);
		await processVideo(selectedFile, activeConfig);
	};

	const toggleConfig = async (
		key: "blurPlates" | "blurFaces" | "blurAudio",
	) => {
		const selectedFile = selectedFileRef.current;
		if (!selectedFile || isProcessing) {
			return;
		}

		const nextConfig = {
			...config,
			[key]: !config[key],
		};

		if (
			!nextConfig.blurPlates &&
			!nextConfig.blurFaces &&
			!nextConfig.blurAudio
		) {
			setErrorMessage(
				"Wybierz co najmniej jedną opcję: twarze, tekst i tablice lub dźwięk.",
			);
			return;
		}

		setConfig(nextConfig);
		await processVideo(selectedFile, nextConfig);
	};

	const hasUploadedMaterial = videoItem !== null;

	return (
		<>
			<div className="flex-1 flex">
				<div className="w-80 bg-slate-900 border-b-0 border-r border-slate-800 p-4 flex flex-col gap-4 shrink-0">
					<div className="flex flex-col space-y-4 mb-4">
						<HeaderSecondary text="Biblioteka materiałów" />
						<ButtonOutline
							onClick={() => {
								fileInputRef.current?.click();
							}}
						>
							<span className="flex items-center justify-center gap-x-1 text-base">
								<PlusIcon size={16} weight="bold" />
								Dodaj materiał
							</span>
						</ButtonOutline>
					</div>
					{hasUploadedMaterial && (
						<div className="flex flex-col space-y-3">
							<VideoCard
								title={videoItem.title}
								info={videoItem.info}
								active={true}
							/>
						</div>
					)}
				</div>

				{hasUploadedMaterial && (
					<div className="flex-1 flex gap-4 p-6">
						<div className="flex-col flex-1">
							<div className="flex items-end gap-3 mb-4">
								<VideoIcon size={28} weight="bold" />
								<HeaderPrimary text={videoItem.title} />
							</div>

							{errorMessage ? (
								<div
									role="alert"
									className="aspect-video rounded-xl overflow-hidden bg-red-950/50 border border-red-700/80 shadow-2xl flex flex-col items-center justify-center p-6 text-center gap-2"
								>
									<span className="text-base font-semibold text-red-300">
										Nie udało się przetworzyć wideo
									</span>
									<p className="text-sm text-red-200/90 max-w-md">
										{errorMessage}
									</p>
								</div>
							) : videoItem.videoUrl ? (
								<video
									src={videoItem.videoUrl}
									controls
									className="w-full aspect-video rounded-xl overflow-hidden bg-black border border-slate-800 shadow-2xl"
								/>
							) : (
								<div className="aspect-video rounded-xl overflow-hidden bg-linear-to-br from-stone-600 via-slate-700 to-slate-800 border border-slate-800 shadow-2xl select-none group flex items-center justify-center">
									{isProcessing && (
										<span className="text-sm font-medium text-slate-200">
											Przetwarzanie wideo...
										</span>
									)}
								</div>
							)}
						</div>

						<div className="flex-col w-100">
							<Box>
								<div className="mb-4">
									<HeaderTertiary text="Konfiguracja pseudonimizacji" />
								</div>
								<div className="flex flex-col gap-3">
									<button
										type="button"
										disabled={isProcessing}
										onClick={() => toggleConfig("blurFaces")}
										aria-pressed={config.blurFaces}
										className="flex w-full items-center justify-between bg-slate-800/80 border border-slate-700/80 rounded-xl px-4 py-3 text-left cursor-pointer disabled:cursor-wait disabled:opacity-70"
									>
										<div className="flex items-center gap-3">
											<ScanSmileyIcon size={24} />
											<span className="text-sm font-medium text-slate-100">
												Twarze
											</span>
										</div>
										{config.blurFaces ? (
											<span className="text-teal-500">
												<CheckIcon
													size={28}
													weight="fill"
												/>
											</span>
										) : (
											<span className="text-red-500">
												<XIcon
													size={28}
													weight="fill"
												/>
											</span>
										)}
									</button>

									<button
										type="button"
										disabled={isProcessing}
										onClick={() => toggleConfig("blurPlates")}
										aria-pressed={config.blurPlates}
										className="flex w-full items-center justify-between bg-slate-800/80 border border-slate-700/80 rounded-xl px-4 py-3 text-left cursor-pointer disabled:cursor-wait disabled:opacity-70"
									>
										<div className="flex items-center gap-3">
											<TextAaIcon size={24} />
											<span className="text-sm font-medium text-slate-100">
												Tekst i tablice
											</span>
										</div>
										{config.blurPlates ? (
											<span className="text-teal-500">
												<CheckIcon
													size={28}
													weight="fill"
												/>
											</span>
										) : (
											<span className="text-red-500">
												<XIcon
													size={28}
													weight="fill"
												/>
											</span>
										)}
									</button>

									<button
										type="button"
										disabled={isProcessing}
										onClick={() => toggleConfig("blurAudio")}
										aria-pressed={config.blurAudio}
										title="Zmienia barwę głosu w nagraniu"
										className="flex w-full items-center justify-between bg-slate-800/80 border border-slate-700/80 rounded-xl px-4 py-3 text-left cursor-pointer disabled:cursor-wait disabled:opacity-70"
									>
										<div className="flex items-center gap-3">
											<WaveformIcon size={24} />
											<span className="text-sm font-medium text-slate-100">
												Dźwięk
											</span>
										</div>
										{config.blurAudio ? (
											<span className="text-teal-500">
												<CheckIcon
													size={28}
													weight="fill"
												/>
											</span>
										) : (
											<span className="text-red-500">
												<XIcon
													size={28}
													weight="fill"
												/>
											</span>
										)}
									</button>
								</div>
							</Box>
						</div>
					</div>
				)}
			</div>

			<input
				ref={fileInputRef}
				type="file"
				id="file"
				hidden
				onChange={handleFileChange}
				accept=".mp4,.mov"
			/>
		</>
	);
}

export default DemoView;
