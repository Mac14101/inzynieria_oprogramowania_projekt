import { Outlet, useNavigate } from "react-router";
import Box from "../components/Box";
import {
	ActionButton,
	ButtonOutline,
	CancelButton,
} from "../components/Buttons";
import {
	HeaderPrimary,
	HeaderSecondary,
	HeaderTertiary,
} from "../components/Headers";

function ComponentsListView() {
	const navigate = useNavigate();

	const handleOpenModalOnClick = () => {
		navigate("/components/modal");
	};

	return (
		<>
			<div className="p-8 space-y-4">
				<Box className="space-y-4">
					<HeaderPrimary text="Główny nagłówek" />
					<HeaderSecondary text="Poboczny nagłówek" />
					<HeaderTertiary text="Zwykły nagłówek" />
				</Box>
				<Box className="space-y-4">
					<div className="space-x-4">
						<ActionButton>Przycisk akcji</ActionButton>
						<CancelButton>Przycisk anuluj</CancelButton>
						<ButtonOutline>Przycisk outline</ButtonOutline>
					</div>
					<div className="space-x-4">
						<ActionButton onClick={handleOpenModalOnClick}>
							Otwórz modal
						</ActionButton>
					</div>
				</Box>
			</div>
			<Outlet />
		</>
	);
}

export default ComponentsListView;
