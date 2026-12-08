interface TextFieldProps {
	id: string;
}

function TextField({ id }: TextFieldProps) {
	return <input type="text" className="text-field" id={id} />;
}

export default TextField;
