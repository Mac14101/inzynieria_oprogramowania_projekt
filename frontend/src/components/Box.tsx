interface BoxProps {
	children?: React.ReactNode;
	className?: string;
	role?: "dialog";
	"aria-modal"?: "true";
	"aria-label"?: string;
	tabIndex?: number;
	ref?: React.Ref<HTMLDivElement>;
}

function Box({
	children,
	className,
	role,
	"aria-modal": ariaModal,
	"aria-label": ariaLabel,
	tabIndex,
	ref,
}: BoxProps) {
	return (
		<div
			className={`box${className ? " " + className : ""}`}
			role={role}
			aria-modal={ariaModal}
			aria-label={ariaLabel}
			tabIndex={tabIndex}
			ref={ref}
		>
			{children}
		</div>
	);
}

export default Box;
