interface FileFieldProps {
	id: string;
	accept?: string;
	onChange?: (event: React.ChangeEvent<HTMLInputElement>) => void;
}

function FileField({ id, accept, onChange }: FileFieldProps) {
	return (
		<input
			type="file"
			accept={accept}
			className="form-field file-field"
			id={id}
			onChange={onChange}
		/>
	);
}

export default FileField;
