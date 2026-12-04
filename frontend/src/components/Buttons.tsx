interface ButtonProps {
	children: React.ReactNode;
	onClick?: (event: React.MouseEvent<HTMLButtonElement>) => void;
}
interface BaseButtonProps extends ButtonProps {
	buttonClass: string;
}

function Button({
	children,
	buttonClass,
	onClick = () => {},
}: BaseButtonProps) {
	return (
		<button className={`button ${buttonClass}`} onClick={onClick}>
			{children}
		</button>
	);
}

function ActionButton({ children, onClick }: ButtonProps) {
	return (
		<Button
			children={children}
			buttonClass="action-button"
			onClick={onClick}
		/>
	);
}
function CancelButton({ children, onClick }: ButtonProps) {
	return (
		<Button
			children={children}
			buttonClass="cancel-button"
			onClick={onClick}
		/>
	);
}
function ButtonOutline({ children, onClick }: ButtonProps) {
	return (
		<Button
			children={children}
			buttonClass="outline-button"
			onClick={onClick}
		></Button>
	);
}

export { ActionButton, CancelButton, ButtonOutline };
