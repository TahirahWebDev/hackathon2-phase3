// frontend/src/pages/signup.tsx
import React from 'react';
import AuthForm from '../src/components/AuthForm';

const SignupPage: React.FC = () => {
  return <AuthForm isSignup={true} />;
};

export default SignupPage;