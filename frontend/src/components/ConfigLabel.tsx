import { CheckIcon, XIcon } from "@phosphor-icons/react";

interface ConfigLabelProps {
	children: React.ReactNode;
	active?: boolean;
}

function ConfigLabel({ children, active = false }: ConfigLabelProps) {
	return (
		<div
			className="config-label"
			role="group"
			aria-label={active ? "Konfiguracja aktywna" : "Konfiguracja nieaktywna"}
		>
			<div className="config-label-text">{children}</div>
			{active ? (
				<span className="config-label-status active">
					<CheckIcon weight="fill" />
					<span className="sr-only">Aktywne</span>
				</span>
			) : (
				<span className="config-label-status">
					<XIcon weight="fill" />
					<span className="sr-only">Nieaktywne</span>
				</span>
			)}
		</div>
	);
}

export default ConfigLabel;
