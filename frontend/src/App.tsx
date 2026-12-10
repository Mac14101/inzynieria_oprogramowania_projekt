import { Route, Routes } from "react-router";
import MainLayout from "./layouts/MainLayout";
import DemoView from "./layouts/views/DemoView";

function App() {
	return (
		<Routes>
			<Route element={<MainLayout />}>
				<Route path="/" element={<DemoView />} />
			</Route>
		</Routes>
	);
}
export default App;
