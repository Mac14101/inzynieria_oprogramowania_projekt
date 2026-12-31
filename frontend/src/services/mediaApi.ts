const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "";

export interface MediaConfigurationResponse {
	id: string;
	media_id: string;
	text: boolean;
	voice: boolean;
	face: boolean;
}

export interface MediaFileResponse {
	id: string;
	media_id: string;
	path: string;
}

export interface MediaResponse {
	id: string;
	name: string;
	created_at: string;
	status: string;
	original_file: MediaFileResponse | null;
	processed_file: MediaFileResponse | null;
	media_configuration: MediaConfigurationResponse | null;
}

async function request<T>(
	path: string,
	init?: RequestInit,
): Promise<T> {
	const response = await fetch(`${API_BASE_URL}${path}`, init);

	if (!response.ok) {
		throw new Error(`Media API request failed (${response.status})`);
	}

	return response.json() as Promise<T>;
}

export function getMediaList(signal?: AbortSignal): Promise<MediaResponse[]> {
	return request<MediaResponse[]>("/api/media", { signal });
}

export function getMedia(
	mediaId: string,
	signal?: AbortSignal,
): Promise<MediaResponse> {
	return request<MediaResponse>(`/api/media/${mediaId}`, { signal });
}

export function createMedia(
	name: string,
	file: File,
	configuration: { face: boolean; text: boolean; voice: boolean },
	signal?: AbortSignal,
): Promise<MediaResponse> {
	const formData = new FormData();
	formData.append("name", name);
	formData.append("file", file);
	formData.append("face", String(configuration.face));
	formData.append("text", String(configuration.text));
	formData.append("voice", String(configuration.voice));

	return request<MediaResponse>("/api/media", {
		method: "POST",
		body: formData,
		signal,
	});
}
