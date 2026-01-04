// frontend/src/pages/signin.tsx
import React from 'react';
import AuthForm from '../src/components/AuthForm';

const SigninPage: React.FC = () => {
  return <AuthForm isSignup={false} />;
};

export default SigninPage;