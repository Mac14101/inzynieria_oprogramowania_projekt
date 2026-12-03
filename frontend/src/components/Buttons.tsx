interface ButtonProps {
	children: React.ReactNode;
}
interface BaseButtonProps extends ButtonProps {
	buttonClass: string;
}

function Button({ children, buttonClass }: BaseButtonProps) {
	return <button className={`button ${buttonClass}`}>{children}</button>;
}

function ActionButton({ children }: ButtonProps) {
	return <Button children={children} buttonClass="action-button" />;
}
function CancelButton({ children }: ButtonProps) {
	return <Button children={children} buttonClass="cancel-button" />;
}

export { ActionButton, CancelButton };
