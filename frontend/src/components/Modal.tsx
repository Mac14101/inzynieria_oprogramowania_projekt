import Box from "./Box";

interface ModalBackgroundProps {
	children: React.ReactNode;
}

function ModalBackground({ children }: ModalBackgroundProps) {
	return <div className="modal-background">{children}</div>;
}

interface ModalProps {
	children?: React.ReactNode;
	className?: string;
}

function Modal({ children, className = "" }: ModalProps) {
	return (
		<ModalBackground>
			<Box className={className}>{children}</Box>
		</ModalBackground>
	);
}

export default Modal;
