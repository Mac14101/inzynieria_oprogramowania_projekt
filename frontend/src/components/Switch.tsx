interface SwitchProps {
	children: React.ReactNode;
	isActive: () => boolean;
	onClick: () => void;
	label: string;
}

function Switch({ children, isActive, onClick, label }: SwitchProps) {
	return (
		<div className="flex justify-between items-center gap-4">
			<div className="flex min-w-0 items-center gap-2">{children}</div>
			<div className="shrink-0 pl-2">
				<button
					type="button"
					role="switch"
					aria-label={label}
					aria-checked={isActive()}
					className={`switch${isActive() ? " active" : ""}`}
					onClick={onClick}
				>
					<span className="switch-status"></span>
				</button>
			</div>
		</div>
	);
}

export default Switch;
