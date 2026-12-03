import { Route, Routes } from "react-router";
import ComponentsListView from "./layouts/ComponentsListView";
import MainLayout from "./layouts/MainLayout";

function App() {
	return (
		<Routes>
			<Route index element={<MainLayout />} />
			<Route path="components" element={<ComponentsListView />} />
		</Routes>
	);
}
export default App;
