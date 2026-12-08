interface TextFieldProps {
	id: string;
}

function TextField({ id }: TextFieldProps) {
	return <input type="text" className="form-field text-field" id={id} />;
}

export default TextField;
