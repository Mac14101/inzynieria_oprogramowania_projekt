import { Route, Routes } from "react-router";
import ComponentsListView from "./layouts/ComponentsListView";
import MainLayout from "./layouts/MainLayout";
import ComponentsModalView from "./layouts/ComponentsModalView";

function App() {
	return (
		<Routes>
			<Route index element={<MainLayout />} />
			<Route path="components" element={<ComponentsListView />}>
				<Route path="modal" element={<ComponentsModalView />} />
			</Route>
		</Routes>
	);
}
export default App;
