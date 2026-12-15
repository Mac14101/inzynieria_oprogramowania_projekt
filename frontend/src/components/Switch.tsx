interface SwitchProps {
	children: React.ReactNode;
	isActive: () => boolean;
	onClick: (event: React.MouseEvent<HTMLSpanElement>) => void;
}

function Switch({ children, isActive, onClick }: SwitchProps) {
	return (
		<div className="flex justify-between items-center">
			<div className="flex items-center gap-2">{children}</div>
			<div>
				<span
					className={`switch${isActive() ? " active" : ""}`}
					onClick={onClick}
				>
					<span className="switch-status"></span>
				</span>
			</div>
		</div>
	);
}

export default Switch;
