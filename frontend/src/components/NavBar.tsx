import { VideoCameraIcon } from "@phosphor-icons/react";

function NavBar() {
	return (
		<header className="navbar">
			<div className="navbar-logo">
				<div className="icon">
					<VideoCameraIcon size={14} weight="bold" />
				</div>
				<span className="text">ReportersWatch</span>
			</div>
		</header>
	);
}

export default NavBar;
