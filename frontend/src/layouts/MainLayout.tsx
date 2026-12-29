import { Outlet } from "react-router";
import NavBar from "../components/NavBar";

function MainLayout() {
	return (
		<>
			<a className="skip-link" href="#main-content">
				Przejdź do treści
			</a>
			<NavBar />
			<main id="main-content" className="flex-1 flex flex-col" tabIndex={-1}>
				<Outlet />
			</main>
		</>
	);
}

export default MainLayout;
