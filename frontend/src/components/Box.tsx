interface BoxProps {
	children?: React.ReactNode;
	className?: string;
}

function Box({ children, className }: BoxProps) {
	return (
		<div className={`box${className ? " " + className : ""}`}>
			{children}
		</div>
	);
}

export default Box;
