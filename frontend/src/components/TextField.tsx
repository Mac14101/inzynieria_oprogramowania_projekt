interface TextFieldProps {
	id: string;
	value?: string;
	onChange?: (event: React.ChangeEvent<HTMLInputElement>) => void;
	maxLength?: number;
}

function TextField({ id, value, onChange, maxLength }: TextFieldProps) {
	return (
		<input
			type="text"
			className="form-field text-field"
			id={id}
			value={value}
			onChange={onChange}
			maxLength={maxLength}
		/>
	);
}

export default TextField;
