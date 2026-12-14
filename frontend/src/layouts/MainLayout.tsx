import { Outlet } from "react-router";

function MainLayout() {
	return (
		<>
			<h1>MainLayout</h1>
			<Outlet />
		</>
	);
}

export default MainLayout;
