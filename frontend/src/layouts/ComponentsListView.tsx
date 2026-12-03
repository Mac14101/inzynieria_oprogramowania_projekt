import Box from "../components/Box";
import { ActionButton, CancelButton } from "../components/Buttons";
import {
	HeaderPrimary,
	HeaderSecondary,
	HeaderTertiary,
} from "../components/Headers";

function ComponentsListView() {
	return (
		<div className="p-8 space-y-4">
			<Box className="space-y-4">
				<HeaderPrimary text="Główny nagłówek" />
				<HeaderSecondary text="Poboczny nagłówek" />
				<HeaderTertiary text="Zwykły nagłówek" />
			</Box>
			<Box className="space-x-4">
				<ActionButton>Przycisk akcji</ActionButton>
				<CancelButton>Przycisk anuluj</CancelButton>
			</Box>
		</div>
	);
}

export default ComponentsListView;
