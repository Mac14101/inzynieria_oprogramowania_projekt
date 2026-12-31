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

async function request<T>(path: string, signal?: AbortSignal): Promise<T> {
	const response = await fetch(`${API_BASE_URL}${path}`, { signal });

	if (!response.ok) {
		throw new Error(`Media API request failed (${response.status})`);
	}

	return response.json() as Promise<T>;
}

export function getMediaList(signal?: AbortSignal): Promise<MediaResponse[]> {
	return request<MediaResponse[]>("/api/media", signal);
}

export function getMedia(
	mediaId: string,
	signal?: AbortSignal,
): Promise<MediaResponse> {
	return request<MediaResponse>(`/api/media/${mediaId}`, signal);
}
