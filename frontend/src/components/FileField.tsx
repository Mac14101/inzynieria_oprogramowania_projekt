interface FileFieldProps {
	id: string;
	accept?: string;
}

function FileField({ id, accept }: FileFieldProps) {
	return (
		<input
			type="file"
			accept={accept}
			className="form-field file-field"
			id={id}
		/>
	);
}

export default FileField;
