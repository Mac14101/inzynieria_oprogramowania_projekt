interface ButtonProps {
	children: React.ReactNode;
	onClick?: (event: React.MouseEvent<HTMLButtonElement>) => void;
	type?: "button" | "submit" | "reset";
}
interface BaseButtonProps extends ButtonProps {
	buttonClass: string;
}

function Button({
	children,
	buttonClass,
	onClick = () => {},
	type = "button",
}: BaseButtonProps) {
	return (
		<button type={type} className={`button ${buttonClass}`} onClick={onClick}>
			{children}
		</button>
	);
}

function ActionButton({ children, onClick, type }: ButtonProps) {
	return (
		<Button
			children={children}
			buttonClass="action-button"
			onClick={onClick}
			type={type}
		/>
	);
}
function CancelButton({ children, onClick, type }: ButtonProps) {
	return (
		<Button
			children={children}
			buttonClass="cancel-button"
			onClick={onClick}
			type={type}
		/>
	);
}
function ButtonOutline({ children, onClick, type }: ButtonProps) {
	return (
		<Button
			children={children}
			buttonClass="outline-button"
			onClick={onClick}
			type={type}
		></Button>
	);
}

export { ActionButton, CancelButton, ButtonOutline };
