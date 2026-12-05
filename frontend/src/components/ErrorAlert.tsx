interface ErrorAlertProps {
  message: string | null;
  onClose?: () => void;
}

export function ErrorAlert({ message, onClose }: ErrorAlertProps) {
  if (!message) return null;

  return (
    <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded relative">
      {onClose && (
        <button
          onClick={onClose}
          className="absolute right-2 top-2 text-red-600 hover:text-red-800"
        >
          ✕
        </button>
      )}
      {message}
    </div>
  );
}
