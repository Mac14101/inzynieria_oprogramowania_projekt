interface HeaderProps {
	text?: string;
}

function HeaderPrimary({ text }: HeaderProps) {
	return <h1 className="header-primary">{text}</h1>;
}
function HeaderSecondary({ text }: HeaderProps) {
	return <h2 className="header-secondary">{text}</h2>;
}
function HeaderTertiary({ text }: HeaderProps) {
	return <h2 className="header-tertiary">{text}</h2>;
}

export { HeaderPrimary, HeaderSecondary, HeaderTertiary };
