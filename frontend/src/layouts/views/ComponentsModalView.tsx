import { useNavigate } from "react-router";
import { CancelButton } from "../../components/Buttons";
import Modal from "../../components/Modal";

function ComponentsModalView() {
	const navigate = useNavigate();

	const handleModalCloseOnClick = () => {
		navigate("/components");
	};

	return (
		<Modal
			className="w-full max-w-100 h-[calc(100vh-2rem)] max-h-100"
			label="Okno komponentu"
			onClose={handleModalCloseOnClick}
		>
			<div className="w-full h-full flex flex-col justify-between items-center">
				<h1>Modal</h1>
				<CancelButton onClick={handleModalCloseOnClick}>
					Zamknij
				</CancelButton>
			</div>
		</Modal>
	);
}
export default ComponentsModalView;
