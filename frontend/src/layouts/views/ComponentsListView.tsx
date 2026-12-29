import { useState } from "react";
import { Outlet, useNavigate } from "react-router";
import Box from "../../components/Box";
import {
	ActionButton,
	ButtonOutline,
	CancelButton,
} from "../../components/Buttons";
import {
	HeaderPrimary,
	HeaderSecondary,
	HeaderTertiary,
} from "../../components/Headers";
import Switch from "../../components/Switch";
import FormLabel from "../../components/FormLabel";
import TextField from "../../components/TextField";
import FileField from "../../components/FileField";
import VideoCard from "../../components/VideoCard";
import NavBar from "../../components/NavBar";
import ConfigLabel from "../../components/ConfigLabel";
import { SquareIcon } from "@phosphor-icons/react";

function ComponentsListView() {
	const navigate = useNavigate();

	const handleOpenModalOnClick = () => {
		navigate("/components/modal");
	};

	const [active, setActive] = useState<boolean>(false);

	return (
		<div className="flex flex-1 flex-col">
			<NavBar />
			<div className="p-8 space-y-4">
				<Box className="space-y-4">
					<HeaderPrimary text="Główny nagłówek" />
					<HeaderSecondary text="Poboczny nagłówek" />
					<HeaderTertiary text="Zwykły nagłówek" />
				</Box>
				<Box className="space-y-4">
					<div>
						<HeaderPrimary text="Przyciski" />
					</div>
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
				<Box className="space-y-4">
					<div>
						<HeaderPrimary text="Kontrolki formularzy" />
					</div>
					<div className="w-1/3">
						<Switch
							label="Przełącznik"
							isActive={() => active}
							onClick={() => {
								setActive(() => !active);
							}}
						>
							<span className="font-semibold">Przełącznik</span>
						</Switch>
					</div>
					<div className="w-1/3">
						<Switch
							label="Drugi przełącznik"
							isActive={() => active}
							onClick={() => {
								setActive(() => !active);
							}}
						>
							<span className="font-semibold">Przełącznik</span>
						</Switch>
					</div>
					<div>
						<FormLabel text="Label" />
					</div>
					<div>
						<FormLabel
							text="Przykładowe pole tekstowe"
							htmlFor="text-field"
						/>
						<TextField id="text-field" />
					</div>
					<div>
						<FormLabel
							text="Przykładowe pole z plikiem"
							htmlFor="file-field"
						/>
						<FileField id="file-field" accept=".mp4" />
					</div>
				</Box>
				<Box>
					<div className="flex flex-col space-y-6 w-80">
						<VideoCard
							title="Przykładowe wideo"
							info={["MP4", "1080p", "120MB"]}
						/>
						<VideoCard
							title="Przykładowe wideo"
							info={["MP4", "1080p", "120MB"]}
							active={true}
						/>
					</div>
				</Box>
				<Box>
					<div className="w-80">
						<ConfigLabel>
							<SquareIcon weight="fill" className="text-3xl" />
							<span className="text-sm font-medium text-slate-100">
								Przykład
							</span>
						</ConfigLabel>
					</div>
				</Box>
			</div>
			<Outlet />
		</div>
	);
}

export default ComponentsListView;
