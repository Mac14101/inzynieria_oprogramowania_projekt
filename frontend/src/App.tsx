import { Navigate, Route, Routes } from "react-router";
import MainLayout from "./layouts/MainLayout";
import VideoListView from "./layouts/views/VideoListView";
import VideoView from "./layouts/views/VideoView";
import NewVideoModalView from "./layouts/views/NewVideoModalView";

function App() {
	return (
		<Routes>
			<Route element={<MainLayout />}>
				<Route index element={<Navigate to="/video" />} />
				<Route path="video" element={<VideoListView />}>
					<Route path="new" element={<NewVideoModalView />} />
					<Route path=":videoId" element={<VideoView />}>
						<Route path="new" element={<NewVideoModalView />} />
					</Route>
				</Route>
				<Route path="*" element={<Navigate to="/video" />} />
			</Route>
		</Routes>
	);
}
export default App;
