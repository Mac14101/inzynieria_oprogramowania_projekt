import Box from "./Box";
import { useEffect, useRef } from "react";
import { createPortal } from "react-dom";

interface ModalBackgroundProps {
	children: React.ReactNode;
}

function ModalBackground({ children }: ModalBackgroundProps) {
	return <div className="modal-background">{children}</div>;
}

interface ModalProps {
	children?: React.ReactNode;
	className?: string;
	label: string;
	onClose?: () => void;
}

function Modal({
	children,
	className = "",
	label,
	onClose,
}: ModalProps) {
	const dialogRef = useRef<HTMLDivElement>(null);
	const onCloseRef = useRef(onClose);
	onCloseRef.current = onClose;

	useEffect(() => {
		const previouslyFocused = document.activeElement as HTMLElement | null;
		const dialog = dialogRef.current;
		const applicationRoot = document.getElementById("root");
		const focusableSelector =
			'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';
		applicationRoot?.setAttribute("inert", "");

		const focusableElements = () =>
			Array.from(
				dialog?.querySelectorAll<HTMLElement>(focusableSelector) ?? [],
			).filter((element) => !element.hasAttribute("aria-hidden"));

		focusableElements()[0]?.focus();

		const handleKeyDown = (event: KeyboardEvent) => {
			if (event.key === "Escape" && onCloseRef.current) {
				event.preventDefault();
				onCloseRef.current();
				return;
			}

			if (event.key !== "Tab") {
				return;
			}

			const elements = focusableElements();
			const first = elements[0];
			const last = elements[elements.length - 1];

			if (!first || !last) {
				event.preventDefault();
				dialog?.focus();
				return;
			}

			if (event.shiftKey && document.activeElement === first) {
				event.preventDefault();
				last.focus();
			} else if (!event.shiftKey && document.activeElement === last) {
				event.preventDefault();
				first.focus();
			}
		};

		document.addEventListener("keydown", handleKeyDown);
		return () => {
			document.removeEventListener("keydown", handleKeyDown);
			applicationRoot?.removeAttribute("inert");
			previouslyFocused?.focus();
		};
	}, []);

	return createPortal(
		<ModalBackground>
			<Box
				className={className}
				role="dialog"
				aria-modal="true"
				aria-label={label}
				tabIndex={-1}
				ref={dialogRef}
			>
				{children}
			</Box>
		</ModalBackground>,
		document.body,
	);
}

export default Modal;
