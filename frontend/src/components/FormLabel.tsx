interface FormLabelProps {
	text: string;
	htmlFor?: string;
}

function FormLabel({ text, htmlFor = "" }: FormLabelProps) {
	return (
		<label className="form-label" htmlFor={htmlFor}>
			{text}
		</label>
	);
}

export default FormLabel;
